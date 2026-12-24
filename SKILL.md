---
name: capacitor-wrap-guard
description: Audit an existing Capacitor Android wrapper before sync, build, signed upgrade, or Google Play release. Use for pre-wrap readiness, whether a web change needs a rebuild, WebView regressions, safe areas, Back, widgets, media sessions, alarms, offline storage, and release verification.
---

# Capacitor Wrap Guard

Prevent avoidable rebuilds and release regressions. Operate on the existing app and its actual production wrapper. Browser success, native compilation, a merged PR, and an installed signed release are different evidence.

## 1. Establish the candidate

Identify the source checkout, actual Android wrapper, intended web commit/deployment, installed version, application ID, signing continuity, and target device(s). Record unknowns, including if only a development fixture is available. Inspect existing instructions, package scripts, configuration, lockfile, Android manifest/Gradle, and relevant release documentation before proposing commands. Do not read secrets or signing passwords.

Determine whether the user wants an audit/plan, a narrow fix, or a build. A read-only preflight is the default. Do not create a new Capacitor project, replace the wrapper, change the package identity, delete user data, migrate production data, sign, upload, publish, or merge merely because this skill was invoked. Follow the owner's authorization for each external mutation.

## 2. Classify the update before building

- **Hosted web-only**: if an existing wrapper intentionally loads the hosted site, confirm the deployed web version, its offline/error path, and compatibility with the installed native bridge. A native rebuild may not be necessary. Capacitor documents remote `server.url` for development/live reload rather than production; audit the existing architecture, do not silently convert it.
- **Bundled web assets**: a change reaching the installed app needs a new bundle/sync and candidate. Confirm the configured `webDir` and actual packaged files.
- **Native**: plugin, Java/Kotlin, manifest, permissions, resources, widgets, native media/notification integration, or signing/config changes require a native candidate. Batch authorized native changes and reuse the established wrapper.
- **Unknown**: inspect the installed/configured strategy; don't promise "no rebuild" from a web diff alone.

Use the user's real checkout and actual package namespace, not a fixture. Separate web version, wrapper version, and Play versionCode.

## 3. Preflight and release gates

Run the optional read-only triage against the wrapper root for repeatable static findings:

```sh
python3 /path/to/capacitor-wrap-guard/scripts/preflight.py /path/to/existing-wrapper
```

It does not execute app code, install dependencies, build, access the network, or prove runtime safety. It needs Python 3.10+; add `--json` for machine-readable output. If Python is unavailable, make the same checks by hand and say the scanner was not run.

Read the output by level:

- `BLOCKER` (exit code 2): resolve or explain before any release build.
- `REVIEW`: check manually and record what you found. A JS/TS config is never evaluated, so its `webDir`, `server.url` and debug flags are unchecked until you read the file.
- `OBSERVED`: a static fact, not a passed gate.

Exit code 0 means no static blocker was found, not that the release is approved.

Read [the 58-point regression matrix](references/pre-wrap-checklist.md). Apply relevant gates; mark irrelevant features N/A with reasons. Read [build and release workflow](references/release-workflow.md) for the real commands and release evidence; check [official sources](references/official-sources.md) for changing Android/Play requirements.

For every affected screen/feature, test the browser and actual WebView where feasible. Test exact-head CI plus native compile when relevant, then physical device behavior for device-specific issues. If unavailable, report NOT TESTED; do not treat simulated insets, a fixture wrapper, a passing screenshot, or a launcher mock as physical-device evidence.

Critical gates include:

- Safe areas on all edges after Back, rotate/fold, cold start, resume and continuous-player navigation.
- Android Back closes the topmost UI, preserves playback and navigation, and exits normally only from the proper root.
- Cold and warm native widget intents resolve the correct deployed subpath; real launcher cells and existing instances remain usable.
- Media session, audio focus, lockscreen/headset controls, foreground service, notification/alarm behavior while backgrounded; no claim that normal playback survives force-stop or process death without proof.
- Offline downloaded content and in-place signed upgrade preserve existing user data; no blanket cache deletion, especially on shared origins.
- Package ID/signing continuity, increasing Play versionCode, compatible Capacitor/Gradle/toolchain, current Play policy, permissions, release APK/AAB and device verification.

## 4. Output a decision, not a guess

Use [the release report template](references/release-report.md). Label each result PASS, FAIL, NOT TESTED, or N/A and attach evidence from the exact candidate; write the scope of each test. A mandatory gate that is FAIL or NOT TESTED blocks production rollout until resolved. A web-only change still needs hosted version, cache and installed-bridge compatibility evidence. Don't claim all checks passed if any device or production check is unverified.

For a defect, reproduce the smallest case, explain evidence, fix only within authorized scope, rerun affected gates and a smoke suite. Do not weaken tests, repeatedly rebuild for uninvestigated failures, or change unrelated app behavior. If a tool or source cannot establish a fact, state the blocker and the exact next check.
