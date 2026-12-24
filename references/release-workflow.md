# Build and release workflow

## Existing wrapper, never regenerate

1. Identify source and wrapper roots; inspect `git status --short`, exact revisions, configuration, lockfile, project release docs and existing guarded synchronization scripts. Determine whether local edits are expected; avoid overwriting them. The production application's identity may differ from a development fixture. Treat production data, secrets, package ID and signing identity as preserved invariants.
2. Inventory actual build and test commands from project scripts. Run project-provided verification, type-check, lint, build and tests as relevant. Do not blindly assume npm or a particular bundler. With npm and a reviewed lockfile, use the project's established install procedure; get approval if a command would install or modify dependencies outside the requested scope.
3. Inspect the source-to-wrapper sync script, first in its documented check/dry-run mode when supported. Treat missing or stale native resources, plugin registrations, namespace substitutions, intent routes and unexpected edits as blockers. A `--check` flag is not universal; verify documentation before invoking. Sync only after authorization; rerun the check to show expected mappings are current.
4. For bundled assets confirm build output matches `webDir`, has an index with a head element, required fonts/workers/wasm/JSON and the correct service-worker cache version. For an existing remote wrapper, validate deployed URL/subpath, HTTPS, offline recovery and installed-bridge compatibility. Do not change architecture automatically.

## Example commands (adapt to the actual project)

These examples are not a mandatory command sequence. inspect available scripts and authorization first.

```sh
# Existing source: choose only actual package scripts.
git status --short
npm run
# e.g. npm run verify, npm run typecheck, npm run lint, npm run build, npm test
# use the repo's documented guarded sync/check command if supplied

# Existing wrapper only, once native candidate preparation is authorized:
npx cap sync android
cd android
./gradlew :app:assembleDebug
# Windows: gradlew.bat :app:assembleDebug
```

Use the wrapper's actual Gradle module and variant. Check Android SDK, JDK, AGP, Gradle, Capacitor platform/core/CLI and plugin compatibility against the installed major versions. Do not run `cap init`, `cap add android`, signing, bundle release or upload as a default next step. Inspect actual merged manifest and build outputs. If the project has release-specific checks, use them rather than invent equivalent tests.

## Physical-device session

- Use a test device or emulator; for OEM launcher behavior test the actual intended physical launcher, both old widget instances and newly added ones.
- With the approved test candidate, seed data on the prior installed build, perform signed in-place update using the established track; never uninstall a production copy to install a differently signed debug APK.
- Exercise cold start, online, airplane mode, flaky/offline reconnect, navigation, dialogs, status/cutout/navigation bars, orientation/fold, both system Back modes where available.
- Test relevant widgets, media, lock screen, Bluetooth, call interruption, notification permission, alarm permission, scheduling, camera/mic denial/revocation, file reader/export/share, accessibility, RTL and font scaling.
- Keep screenshots/logs and record package/version, source/wrapper revisions, device, OS, WebView and test date. Use non-sensitive test data and authorized audio/content only. Don't log private content or tokens.
- Confirm app-signed upgrade retains preferences, progress, bookmarks, favorites, counters, downloads and native settings/widgets. Explicitly disclose any non-migrated data and offer retry/redownload. Normal Android process death, swipe-away, reboot and explicit force-stop have different semantics.
- Review actual Google Play pre-launch report for authorized internal testing; it cannot substitute for physical launcher/media tests.

GO only after relevant mandatory gates are proven for the exact release candidate; production publication requires its own authorization. If a native issue appears, keep production intact and batch a narrowly scoped correction into the next candidate. Verify installed version and rollout separately after release. A rollback must preserve data, remain compatible with the installed native bridge and avoid a lower Android versionCode.
