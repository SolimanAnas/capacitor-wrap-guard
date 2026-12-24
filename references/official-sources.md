# Official sources and policy checks

Check current official documentation for the installed Capacitor/plugin major, Android target/device and distribution track. Values in policy pages change: do not hard-code a historical API threshold, extension date or SDK/toolchain requirement.

- [Capacitor configuration](https://capacitorjs.com/docs/config) — especially webDir, server.url caveat, navigation and error handling.
- [Capacitor Android setup](https://capacitorjs.com/docs/android/configuration), [App plugin](https://capacitorjs.com/docs/apis/app), [Local Notifications](https://capacitorjs.com/docs/apis/local-notifications).
- [Android edge-to-edge](https://developer.android.com/develop/ui/views/layout/edge-to-edge), [widget layout](https://developer.android.com/develop/ui/views/appwidgets/layouts), [WebView native bridge risks](https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges), [file inclusion](https://developer.android.com/privacy-and-security/risks/webview-unsafe-file-inclusion).
- [Background media playback](https://developer.android.com/media/media3/session/background-playback), [audio focus](https://developer.android.com/media/optimize/audio-focus), [app update identity](https://developer.android.com/google/play/app-updates).
- [16 KB page size compatibility](https://developer.android.com/guide/practices/page-sizes) — check all packaged native libraries and dependencies where relevant.
- [Google Play target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878), [foreground service requirements](https://support.google.com/googleplay/android-developer/answer/13392821), [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469), [pre-launch reports](https://support.google.com/googleplay/android-developer/answer/9842757), [testing tracks](https://support.google.com/googleplay/android-developer/answer/9845334).

When offline, report the policy lookup as pending. Never claim approval or compliance solely from a static manifest or an out-of-date policy snapshot.
