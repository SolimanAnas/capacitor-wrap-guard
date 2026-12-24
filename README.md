# Capacitor Wrap Guard

![Capacitor Wrap Guard — Android release engineering, 58 release gates, read-only scanner, Codex and Claude Code](assets/wrap-guard-banner.svg)

[![CI](https://github.com/SolimanAnas/capacitor-wrap-guard/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SolimanAnas/capacitor-wrap-guard/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-12b886)](SKILL.md)

**Stop rebuilding. Start verifying.**

Capacitor Wrap Guard is a reusable Android release-readiness **Agent Skill** and **read-only preflight scanner** for Codex, Claude Code, and developers wrapping web apps or PWAs with Capacitor.

Browser tests can be green while Android Back exits the app, safe areas disappear, widgets open the wrong route, or the media notification stops working. Wrap Guard turns those recurring WebView regressions into actionable release gates so you can test the right candidate **before** rebuilding or publishing to Google Play.

[Quick start](#quick-start) · [58-point checklist](references/pre-wrap-checklist.md) · [Scanner](#run-the-read-only-scanner) · [Release report](references/release-report.md)

## Quick start

Install the skill with the [Skills CLI](https://www.skills.sh/docs/faq):

```sh
npx skills add SolimanAnas/capacitor-wrap-guard
```

Or manually clone this repository into your project's skill directory without overwriting an existing folder:

```sh
# Codex, from the app repository root
git clone https://github.com/SolimanAnas/capacitor-wrap-guard.git .agents/skills/capacitor-wrap-guard

# Claude Code, from the app repository root
git clone https://github.com/SolimanAnas/capacitor-wrap-guard.git .claude/skills/capacitor-wrap-guard
```

Codex:

```text
$capacitor-wrap-guard Audit my existing Android wrapper before the next build. Read-only; tell me what blocks release.
```

Claude Code:

```text
/capacitor-wrap-guard Audit my existing Android wrapper. Tell me whether a rebuild is required and what must pass on a real device.
```

The [Agent Skill](SKILL.md) uses ordinary files and instructions: no server, API key, or paid service is required. Check your agent's current skill installation guidance for available locations: [Codex](https://developers.openai.com/codex/skills) · [Claude Code](https://code.claude.com/docs/en/skills).

## What it guards against

| Failure mode                             | Wrap Guard's release check                                                                                     |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Browser works, Android does not          | Reproduce on the actual Capacitor WebView; check bridge, permissions and lifecycle.                            |
| Status bar overlaps content              | Verify safe areas, Android edge-to-edge, rotation, fold and Back.                                              |
| Widget opens a 404 or clips              | Verify public URL/subpath, cold and warm intents, widget resize on real launchers.                             |
| Audio controls disappear                 | Verify media session, lockscreen, notification, headset and audio focus.                                       |
| Offline files vanish after update        | Check service worker version and cache isolation; preserve user downloads.                                     |
| Installed app keeps stale web assets     | Identify hosted versus bundled strategy and the exact versions.                                                |
| Google Play rejects or breaks an upgrade | Verify applicationId, signing, versionCode, current target API/16 KB requirements and in-place data retention. |

The full [58-point Android regression checklist](references/pre-wrap-checklist.md) also covers notification permissions, exact alarms, PDF/file access, security, RTL/accessibility, performance, and release evidence. It prioritizes applicable mandatory gates and marks untested items honestly.

## Run the read-only scanner

Python 3.10+ required; standard library only. Run this from the skill repository or use the absolute path to its script.

```sh
python3 scripts/preflight.py /path/to/existing-wrapper
python3 scripts/preflight.py /path/to/existing-wrapper --json
```

Example excerpt for an intentionally misconfigured test wrapper:

```text
# Wrap Guard static preflight
Asset strategy: remote | Static blockers: 2
- [BLOCKER] REMOTE_CLEARTEXT: remote wrapper uses HTTP
- [BLOCKER] REMOTE_LOOPBACK: remote URL points to a development host
- [REVIEW] REMOTE_ARCHITECTURE: verify trusted origin and offline recovery
Release: NOT TESTED
```

This excerpt is condensed from scanner output, not a production audit.

| Result     | Meaning                                                               |
| ---------- | --------------------------------------------------------------------- |
| BLOCKER    | A static issue needs resolution before release. Exit code 2.          |
| REVIEW     | Inspect manually; for example, dynamic JS/TS config is not evaluated. |
| OBSERVED   | A source fact, not a passed runtime check.                            |
| NOT TESTED | Device or release-level evidence is still required.                   |

Exit 0 means the static scanner found no blocker; it does **not** mean the app is safe to publish. It never executes project scripts, installs dependencies, builds, accesses secrets or the network, modifies files, or signs/uploads an app.

## What you get

- **Rebuild decision:** separate hosted web-only, bundled web, and native changes; reuse the existing wrapper.
- **Regression matrix:** [58 checks](references/pre-wrap-checklist.md), with mandatory and optional gates.
- **Static triage:** [dependency, configuration, and manifest scanner](scripts/preflight.py), including explicit unknowns and machine-readable JSON.
- **Release workflow:** [pre-wrap and real-device procedure](references/release-workflow.md), including signed in-place upgrade.
- **GO/HOLD report:** [evidence template](references/release-report.md), separating failed, untested and not-applicable gates.
- **Official references:** [Capacitor, Android and Google Play documentation](references/official-sources.md), with current-policy checks.

## Frequently asked questions

**Do all Capacitor web fixes require an APK rebuild?** No. First determine how the installed app loads its web content and whether its native bridge stays compatible. Bundled assets and native changes require a new candidate; hosted web-only updates may not. Remote `server.url` has production design risks; the skill does not silently switch architecture.

**Can this replace device testing, QA or Play's pre-launch report?** No. It identifies likely static risks and guides evidence collection. Physical launcher widgets, media controls, permission prompts and signed upgrade behavior still need actual devices.

**Will it overwrite my project or delete old data?** No. The scanner is read-only. The skill preserves the existing wrapper, production package ID, signing identity, databases, settings and offline downloads. Any authorized changes are separate from the audit.

**Does it work without Codex or Claude?** Yes. The checklist, report, and Python scanner can be used manually before Capacitor sync or an Android Studio release.

## Contribute

Real-world regressions make better regression tests. [Open an issue](https://github.com/SolimanAnas/capacitor-wrap-guard/issues/new) with a small reproduction, Capacitor/Android/WebView versions, observed behavior, expected behavior and whether it affects hosted or bundled apps. Remove personal data, signing secrets and private tokens from evidence.

```sh
python3 -m unittest discover -s tests -v
```

CI tests Python 3.10 and 3.13 and checks repository formatting.

If this saves you an unnecessary rebuild, **star the repository** and share it with another Capacitor developer.

> Browser green ≠ native green ≠ Play-signed upgrade green.
