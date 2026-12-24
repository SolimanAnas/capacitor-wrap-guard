# Capacitor Wrap Guard 🛡️

An Agent Skill for safer Android Capacitor wrapping and release audits. Built from recurring real-world WebView regressions and a 58-point regression matrix. It helps decide whether a rebuild is necessary and keeps a passing browser test distinct from an actual signed Android upgrade.

## Quick start

Use the repository as a skill folder. It needs no MCP server, API key, or paid service. The optional static scanner uses Python 3.10+ standard library only.

For Codex, clone into a project skill directory from the app repository root (or download the folder and copy it there):

```sh
mkdir -p .agents/skills
git clone https://github.com/SolimanAnas/capacitor-wrap-guard.git .agents/skills/capacitor-wrap-guard
```

Invoke in Codex: `$capacitor-wrap-guard Audit my existing Android wrapper before the next build. Do not change anything.`

For Claude Code, put the same folder under `.claude/skills/capacitor-wrap-guard/` and invoke `/capacitor-wrap-guard` with the task. See the [Codex skill instructions](https://developers.openai.com/codex/skills) and [Claude Code skill instructions](https://code.claude.com/docs/en/skills). Use a fresh destination rather than overwriting another installed skill.

### Run the optional scanner directly

```sh
python3 scripts/preflight.py /path/to/existing-wrapper
python3 scripts/preflight.py /path/to/existing-wrapper --json
python3 -m unittest discover -s tests -v
```

The scanner is read-only and offline: it does not run package scripts, evaluate JS/TS config, access secrets, mutate the Android project, sign, or upload. It reports observed facts, review items and static blockers. Exit 0 means no static blocker found (not release approval); 2 means at least one blocker; 1 means invalid invocation. Dynamic/ambiguous configuration must be checked manually.

## Contents

- [SKILL.md](SKILL.md): decision workflow and guardrails.
- [58-point checklist](references/pre-wrap-checklist.md): actual release gates and regression coverage.
- [Release workflow](references/release-workflow.md) and [report](references/release-report.md).
- [Official sources](references/official-sources.md): verify changing platform and Play requirements.
- [Static triage script](scripts/preflight.py) and deterministic tests.

**Browser green ≠ native green ≠ Play-signed upgrade green.** The goal is a single well-tested release candidate, not repeated production rebuilds. Existing wrapper, app identity, data, downloads and user choices must be preserved. No production changes without authorization.
