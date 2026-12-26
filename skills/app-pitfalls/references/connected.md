# Connected devices and media

Hardware pairing and playback. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Skip this file for apps with no paired hardware and no audio or video.

Contents: [device-connection](#device-connection) · [media-playback](#media-playback)

## device-connection

**Paired device will not connect or respond.** The dominant complaint for smart-home, camera, and vehicle apps.

Usual causes
- Pairing depends on conditions the user cannot see: 2.4 GHz Wi-Fi only, Bluetooth permission, the local-network permission, location permission for scanning.
- Commands go through a cloud relay. When it is slow or down the app says "offline" for a device that is fine.
- The app shows the last cached state as current, so it believes a car is running or a light is on.
- A command is sent and shown as done with no confirmation from the device.
- App and firmware versions drift apart after an update.
- Live video depends on a peer-to-peer path that some networks block.

Decide before you build
- Local control when the cloud is unreachable.
- A visible command lifecycle: sent, received, done, failed.
- A firmware compatibility table and staged firmware rollout.
- For locks, cars, and alarms: the physical fallback and an honest failure message.

Check in the code
- `device-connection.1` Bluetooth, local network, and location permissions are requested with explanations, and a refusal has a path forward.
- `device-connection.2` Commands time out and resolve to a confirmed state, not an optimistic one.
- `device-connection.3` Device state carries a "last seen" time and the screen shows it.
- `device-connection.4` Reconnection uses backoff.
- `device-connection.5` A firmware version check with a clear message when the app is too new or too old.
- `device-connection.6` Pairing can be retried from the failed step without starting over.
- `device-connection.7` Automatic reconnection backs off and stops when the user disconnected on purpose.
- `device-connection.8` (minor) Each permission is explained before the system prompt.
- `device-connection.9` (minor) The connected device's name and model are shown.

Try it
- Restart the router. Use the app on mobile data, then on the same Wi-Fi.
- Deny the local-network permission.
- Send a command with the device unplugged.
- Update the app while the device keeps old firmware.
- Control one device from two phones.

## media-playback

**Playback, streaming, and calls break.**

Usual causes
- Background audio configuration regresses after an update: the audio session category, the background mode, the foreground service.
- Streams stall at peak hours because of CDN or bitrate-ladder limits.
- Offline downloads sit in purgeable storage, or their license expires unseen.
- A token expires in the middle of a stream.
- Interruptions are not handled: a phone call, another app's audio, headphones disconnecting.

Decide before you build
- Offline rules (expiry, device limit) stated in the product.
- Whether playback continues in the background.

Check in the code
- `media-playback.1` Background audio is declared and the audio session is configured for it.
- `media-playback.2` Interruptions and audio-route changes (a call, headphones unplugged) are handled.
- `media-playback.3` Download location is persistent storage. Licenses renew before expiry.
- `media-playback.4` Playback resumes after switching between Wi-Fi and mobile data.
- `media-playback.5` Playback errors are reported with network and bitrate context.
- `media-playback.6` Playback position is saved periodically and on pause.
- `media-playback.7` Only one player is active at a time.
- `media-playback.8` (minor) Lock-screen and headset controls are wired to the player.
- `media-playback.9` (minor) Buffering looks different from paused.

Try it
- Play, lock the screen, wait ten minutes.
- Take a call during playback.
- Play a download in airplane mode a week after downloading.
- Walk out of Wi-Fi range while streaming.
- Connect and disconnect Bluetooth headphones.
