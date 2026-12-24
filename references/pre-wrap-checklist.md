# 58-point Android release readiness matrix

**P0** = mandatory for an applicable release; **P1** = verify or explicitly accept documented risk before publishing. Mark `PASS / FAIL / NOT TESTED / N/A` with evidence and reason. Mandatory checks that are not tested are not passes. Some checks reflect real web-to-native regressions; others are preventive. Do not infer a defect solely because a check exists.

## A. Candidate and rebuild decision (1–5)

- [ ] 01 P0 — Classify hosted web-only, bundled web, native, or mixed changes. Prove actual strategy and installed bridge compatibility before saying no rebuild.
- [ ] 02 P0 — Record exact source, deployed web, wrapper and installed candidate versions independently.
- [ ] 03 P0 — Preserve existing production applicationId, signing identity and native integration; inspect actual wrapper, not a reference fixture.
- [ ] 04 P0 — Batch authorized native changes; review working tree and configuration before controlled sync.
- [ ] 05 P0 — Existing source verification, CI and native compile run on the exact candidate where applicable; retain logs and investigate failures.

## B. Navigation, system bars and display (6–13)

- [ ] 06 P0 — No top-status-bar overlap or clipping in any reachable route, sticky header, modal, toast or reader; themes, first paint and login/onboarding included.
- [ ] 07 P0 — Respect all four safe-area edges, not just status bar; gesture and three-button navigation, cutouts and landscape. Zero-inset browser must not gain phantom padding.
- [ ] 08 P0 — After route changes, Back, resume, orientation/fold and frames, native insets remain correct without double-padding or fallback loss.
- [ ] 09 P0 — Hardware/system/gesture Back dismisses topmost overlay then navigates previous route; cold deep link/widget returns logically to home; do not accidentally exit on every page.
- [ ] 10 P0 — Back while player is playing/connecting keeps intended playback and floating control; no duplicate session, lost stream or unwanted navigation.
- [ ] 11 P0 — Fixed-fit readers or layouts do not zoom, jump, clip or rescale when headers and floating controls appear. Preserve deliberate zoom mode and access to final content.
- [ ] 12 P1 — Test narrow, wide/folded/unfolded, portrait/landscape, RTL, font scaling, touch targets, keyboard/IME, text input, focus and accessibility.
- [ ] 13 P1 — Installed native wrapper suppresses browser installation prompts where appropriate; standalone browser PWA retains valid install flow and fresh metadata.

## C. Hosted assets, WebView and resilience (14–24)

- [ ] 14 P0 — Cold start online/offline, flaky connection, reconnect and host outage; explicit loading or error recovery, no blank white screen or infinite spinner.
- [ ] 15 P0 — Resolve every route, relative asset, worker/wasm, font, language data, API and shared deep link from real origin/subpath. Never send users to localhost or omit a base path.
- [ ] 16 P0 — Bundled webDir contains correct tested build and index; remote wrapper loads exact approved deployed build rather than assuming local files take effect.
- [ ] 17 P0 — Remote server.url, if intentionally used, is a reviewed production design risk; handle outages, trusted origins, and native bridge/web version skew. Do not change origin silently.
- [ ] 18 P0 — HTTPS, TLS, mixed content, CORS, CSP and redirects; no bypass of certificate errors or permissive cleartext/network exceptions as a quick fix.
- [ ] 19 P0 — Restrict bridge-enabled WebView origins and navigation; external links use safe external/browser handling. Untrusted content cannot invoke native methods.
- [ ] 20 P0 — Worker refresh reaches correct version, old HTML/JS/bridge combinations degrade gracefully, no permanent stale assets. Test prior version to current version.
- [ ] 21 P0 — Cache cleanup is scoped to this app's shell; preserve downloaded content, other app caches and unrelated storage on shared origins. No blanket cache or localStorage deletion.
- [ ] 22 P1 — Login/SSO, approved browser callback, cookies/session, cancellation, account switching and autofill; validate callback destinations.
- [ ] 23 P1 — Files, downloads, PDF readers, offline exports, clipboard, shares, app links and storage permissions. Do not depend on window.open/blob presentation in WebView.
- [ ] 24 P1 — Test low storage, slow/older supported devices, oversized assets, renderer recovery, RAM/battery use, long sessions and WebView updates.

## D. Android notifications, permissions and lifecycle (25–34)

- [ ] 25 P0 — Runtime notification permission allow/deny/revoke and resuming after settings; no unsolicited startup settings prompt.
- [ ] 26 P0 — Exact-alarm permission off/on and deliberate settings tap; offer truthful fallback and reschedule correctly after state changes.
- [ ] 27 P0 — Scheduled alerts/reminders/alarms fire under documented conditions; timezone/DST, reboot, battery restrictions and duplicates tested. Force-stop is not ordinary backgrounding.
- [ ] 28 P0 — Intended notification channel and full requested sound actually play on upgrade and fresh install; user channel settings may persist independently of resources.
- [ ] 29 P1 — Native notification small icon (monochrome/system tint as appropriate) and launcher adaptive/round icons remain legible and correctly packaged.
- [ ] 30 P0 — Microphone, camera, location, sensors and other applicable capabilities: allow, deny, revoke, retry, fallback; no crash from absent plugin or unnecessary permission.
- [ ] 31 P0 — Merged manifest matches features and app store declarations; no broad exported components, excess permissions, private data in intents/logs or incorrect deep-link handlers.
- [ ] 32 P0 — Correct plugin registration, actual namespace, local actions and native/web bridge event contracts after controlled sync.
- [ ] 33 P0 — Background/resume, process reclaim, rotation, notification tap and cold launch do not lose saved state, create duplicate listeners or ghost work.
- [ ] 34 P1 — Game/touch/sensor features if applicable: gesture conflicts, accelerometer permissions/recenter, user-initiated audio, pause/resume, frame-rate stability, saved scores and second-device shared links.

## E. Launcher widgets and media (35–44)

- [ ] 35 P0 — All widget intents open the actual public route/subpath from cold start and warm state; native commands reach the correct existing player.
- [ ] 36 P0 — Default requested cell sizes and resize ranges on target launcher(s), different grids, font scale, fold and rotation. Metadata alone does not prove actual placement.
- [ ] 37 P0 — Test existing widgets on in-place upgrade as well as newly added instances; persist provider identities and isolate instance settings.
- [ ] 38 P1 — Widget artwork, title, state, progress/live indicator, tap feedback, transparency and theme remain legible; no clipping or unintended shadow/ripple.
- [ ] 39 P0 — Widget counters, timestamps, countdowns, updates, saved selection and app-side state remain consistent; avoid duplicate counting.
- [ ] 40 P0 — Only one active media stream/session. Test play/pause/skip/seek (seekable only), warm/cold start, correct metadata/art, state updates and deliberate dismissal cleanup.
- [ ] 41 P0 — System media session and notification/lockscreen controls work on actual WebView/native wrapper; browser Media Session API behavior is not proof.
- [ ] 42 P0 — Interruption/audio focus, phone call, earphone unplug, Bluetooth disconnect/reconnect, headset buttons, screen off and battery saver; pause/duck according to app design.
- [ ] 43 P0 — Background playback service/foreground-service declarations and actual behavior, no unsupported claim that playback survives force-stop/process death.
- [ ] 44 P1 — Stream reconnect/fallback, changes to station/track URLs, favorites/recents, offline audio and missing assets without accidental autoplay.

## F. Data preservation and existing wrapper (45–50)

- [ ] 45 P0 — Signed in-place update from previous distributed version retains settings, bookmarks, favorites, progress, counters, local DB state and downloaded files.
- [ ] 46 P0 — Browser/TWA-to-WebView storage boundaries: any intended migration user-authorized, explicit, idempotent, verified and cancellable; disclose unsupported transfers.
- [ ] 47 P0 — Offline saved files open in an app-compatible reader; resume/scroll/zoom/Back and redownload after interruption; no silent destructive cleanup.
- [ ] 48 P0 — Guarded sync checks actual production namespace, intent actions, registration and existing widget resources; preserve local edits; report expected zero pending afterward only if verified.
- [ ] 49 P1 — Storage quota, Android storage access and revocation, interrupted downloads, disk nearly full and permission return; recover without clear-data.
- [ ] 50 P0 — Never use uninstall, clear-data, dropping/recreating databases, package renaming or project regeneration to make a release test pass.

## G. Build and distribution (51–58)

- [ ] 51 P0 — Check actual Capacitor core/platform/CLI/plugins lockfile versions and compatible Node/JDK/Gradle/AGP/SDK. Confirm build variant/module, not merely a development fixture.
- [ ] 52 P0 — Review actual signed candidate's identity/versionCode increase, package, signing continuity, release manifest, native resources and production WebView debug settings; protect credentials.
- [ ] 53 P0 — Check current Play target API/device category requirements and native 16 KB support/ABI compatibility when applicable; inspect packaged artifacts incl. transitive native libraries.
- [ ] 54 P0 — Check Play Data safety, privacy and actual permission/foreground-service/alarm policies, verified app links and account-deletion obligations where applicable. Do not infer approval.
- [ ] 55 P1 — Store listing names/descriptions, localized screenshots, feature graphic/icon, support/privacy links, accurate current capabilities, distribution rights and release notes.
- [ ] 56 P0 — Debug device tests before authorizing signing; use the existing signed release procedure, test track and actual in-place upgrade on real target devices.
- [ ] 57 P0 — Inspect Play pre-launch report when available; crashes/ANRs, device compatibility, accessibility and permissions. Test physical launcher and media separately.
- [ ] 58 P0 — Final exact-candidate GO/HOLD decision; obtain separate release approval, verify actual post-release deployed and installed versions, track errors and preserve data in rollback.

Platform requirements and policy can change; consult [official sources](official-sources.md).
