#!/usr/bin/env python3
"""Read-only static triage for an existing Capacitor Android wrapper."""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
MAX_BYTES = 2_000_000


def read_inside(root: Path, relative: str) -> str | None:
    """Only inspect explicitly selected, in-tree small text files."""
    path = root / relative
    try:
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            return None
        if resolved.stat().st_size > MAX_BYTES:
            return None
        return resolved.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError, RuntimeError):
        return None


def strip_comments(text: str) -> str:
    """Drop // and /* */ comments while leaving quoted strings (e.g. URLs) intact."""
    pattern = r""""(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|//[^\n]*|/\*.*?\*/"""
    return re.sub(pattern, lambda m: " " if m[0].startswith("/") else m[0], text, flags=re.DOTALL)


def is_local_host(host: str) -> bool:
    if host == "localhost" or host.endswith(".localhost") or host == "10.0.2.2":
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_loopback or address.is_unspecified


def major(value: object) -> int | None:
    # Only simple pinned or range-bound version declarations, not tags/workspaces.
    match = re.fullmatch(r"[~^]?v?(\d+)\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?", str(value))
    return int(match.group(1)) if match else None


def audit(root: Path) -> dict:
    root = root.resolve()
    findings: list[dict] = []

    def emit(level: str, code: str, message: str, file: str | None = None):
        result = {"level": level, "code": code, "message": message}
        if file:
            result["file"] = file
        findings.append(result)

    def load_json(name: str) -> dict | None:
        text = read_inside(root, name)
        if text is None:
            return None
        try:
            value = json.loads(text)
            if isinstance(value, dict):
                return value
        except (ValueError, TypeError):
            pass
        emit("REVIEW", "JSON_UNREADABLE", "JSON not a readable object; inspect manually.", name)
        return None

    package = load_json("package.json")
    if package is None:
        emit("REVIEW", "PACKAGE_UNKNOWN", "No readable package.json at wrapper root.")
    else:
        deps = {}
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            value = package.get(key, {})
            if isinstance(value, dict):
                deps.update(value)
        versions = {name: major(deps.get(name)) for name in
                    ("@capacitor/core", "@capacitor/android", "@capacitor/cli")}
        if all(v is not None for v in versions.values()):
            if len(set(versions.values())) > 1:
                emit("REVIEW", "CAP_MAJOR_MISMATCH", "Declared core, Android and CLI majors differ; verify installed lockfile and compatibility.", "package.json")
            else:
                emit("OBSERVED", "CAP_MAJOR_MATCH", "Declared core, Android and CLI majors align; verify installed versions.", "package.json")
        else:
            emit("REVIEW", "CAP_MAJOR_UNKNOWN", "Not all Capacitor version declarations are simple versions; inspect the lockfile and installed versions.", "package.json")
        if not any(read_inside(root, name) is not None for name in
                   ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")):
            emit("REVIEW", "LOCKFILE_UNKNOWN", "No supported readable lockfile; confirm reproducible dependencies.", "package.json")

    candidates = [n for n in ("capacitor.config.json", "capacitor.config.ts", "capacitor.config.js", "capacitor.config.mjs", "capacitor.config.cjs")
                  if read_inside(root, n) is not None]
    config = None
    strategy = "unknown"
    if len(candidates) != 1:
        emit("REVIEW", "CONFIG_UNKNOWN", "Zero or multiple readable Capacitor configs; identify the effective build config manually.")
    elif candidates[0] != "capacitor.config.json":
        # JavaScript or TypeScript can depend on env and imports; never execute it.
        emit("REVIEW", "DYNAMIC_CONFIG", "JS/TS config not evaluated. Inspect effective webDir, server.url, appId and navigation settings manually.", candidates[0])
    else:
        file = candidates[0]
        config = load_json(file)
        if config is not None:
            server = config.get("server", {})
            if not isinstance(server, dict):
                emit("REVIEW", "SERVER_UNKNOWN", "server settings are not an object.", file)
            else:
                remote = server.get("url")
                if isinstance(remote, str) and remote.strip():
                    strategy = "remote"
                    # No raw URLs, query strings, credentials, or tokens in reports.
                    try:
                        parsed = urlsplit(remote)
                        host = parsed.hostname or ""
                    except ValueError:
                        parsed, host = None, ""
                    if parsed is None or parsed.scheme not in ("http", "https") or not host:
                        emit("BLOCKER", "REMOTE_URL_INVALID", "Remote server URL is not a valid HTTP(S) URL.", file)
                    elif parsed.scheme != "https":
                        emit("BLOCKER", "REMOTE_CLEARTEXT", "Remote wrapper uses HTTP; verify release configuration and resolve insecure transport.", file)
                    if is_local_host(host):
                        emit("BLOCKER", "REMOTE_LOOPBACK", "Remote URL points to loopback/development host; not a distributable release endpoint.", file)
                    emit("REVIEW", "REMOTE_ARCHITECTURE", "server.url is set; confirm intentional architecture, trusted origin, exact public subpath, bridge compatibility and offline recovery.", file)
                elif remote is None or remote == "":
                    strategy = "bundled"
                    directory = config.get("webDir")
                    if not isinstance(directory, str) or not directory.strip():
                        emit("REVIEW", "WEBDIR_UNKNOWN", "Effective webDir not declared; inspect version-specific default and build output.", file)
                    else:
                        try:
                            candidate = (root / directory).resolve()
                            index = candidate / "index.html"
                            outside = not candidate.is_relative_to(root)
                            found = not outside and index.resolve().is_relative_to(root) and index.is_file()
                        except (OSError, ValueError, RuntimeError):
                            emit("REVIEW", "WEBDIR_UNREADABLE", "webDir is not a usable path; inspect it manually.", file)
                        else:
                            if outside:
                                emit("BLOCKER", "WEBDIR_OUTSIDE", "webDir resolves outside the selected wrapper root; verify intended build path before sync.", file)
                            elif found:
                                emit("OBSERVED", "WEBDIR_INDEX_FOUND", "Built index exists; verify exact web revision and packaged assets.", file)
                            else:
                                emit("REVIEW", "WEBDIR_INDEX_MISSING", "Built index missing; may be expected before the authorized build.", file)
                else:
                    emit("REVIEW", "REMOTE_UNKNOWN", "Non-string server.url; inspect effective configuration.", file)
                if server.get("cleartext") is True:
                    emit("REVIEW", "CONFIG_CLEARTEXT", "Cleartext enabled; check release network security configuration.", file)
                navigation = server.get("allowNavigation", [])
                if isinstance(navigation, list) and any(isinstance(v, str) and "*" in v for v in navigation):
                    emit("REVIEW", "NAVIGATION_WILDCARD", "Navigation wildcard present; verify trusted WebView/bridge origin boundaries.", file)

    if config is not None:
        android = config.get("android")
        android = android if isinstance(android, dict) else {}
        for key, code, message in (
            ("webContentsDebuggingEnabled", "CONFIG_WEBVIEW_DEBUG", "WebView debugging forced on; disable for release builds."),
            ("allowMixedContent", "CONFIG_MIXED_CONTENT", "Mixed content allowed; Capacitor does not intend this for production."),
        ):
            if android.get(key, config.get(key)) is True:
                emit("REVIEW", code, message, candidates[0])
        if android.get("path") not in (None, "android"):
            emit("REVIEW", "ANDROID_PATH_CUSTOM", "Custom android.path set; checks below read the default android/ folder, so verify the actual project.", candidates[0])

    manifest = "android/app/src/main/AndroidManifest.xml"
    xml = read_inside(root, manifest)
    if xml is None:
        emit("REVIEW", "MANIFEST_UNKNOWN", "Default Android manifest missing/unreadable; locate actual module and merged release manifest.", manifest)
    else:
        try:
            document = ET.fromstring(xml)
            app = document.find("application")
            if app is not None:
                if app.get(ANDROID + "usesCleartextTraffic") == "true":
                    emit("REVIEW", "MANIFEST_CLEARTEXT", "Source manifest permits cleartext; check effective release manifest/network policy.", manifest)
                if app.get(ANDROID + "debuggable") == "true":
                    emit("REVIEW", "MANIFEST_DEBUGGABLE", "Source manifest declares debuggable; verify merged release artifact.", manifest)
            perms = {element.get(ANDROID + "name") for element in document.findall("uses-permission")}
            features = {
                "android.permission.POST_NOTIFICATIONS": "notification permission",
                "android.permission.SCHEDULE_EXACT_ALARM": "exact alarm permission",
                "android.permission.USE_EXACT_ALARM": "exact alarm permission",
                "android.permission.RECORD_AUDIO": "microphone permission",
                "android.permission.CAMERA": "camera permission",
                "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK": "media playback service permission",
            }
            names = sorted({label for name, label in features.items() if name in perms})
            if names:
                emit("REVIEW", "PERMISSIONS_PRESENT", "Source manifest includes " + ", ".join(names) + "; test runtime permission/declaration requirements.", manifest)
            emit("OBSERVED", "MANIFEST_PARSED", "Source manifest parses; build variants and dependencies can change the merged manifest.", manifest)
        except ET.ParseError:
            emit("REVIEW", "MANIFEST_PARSE_FAILED", "Source manifest could not be parsed; inspect manually.", manifest)

    gradles = [(n, read_inside(root, n)) for n in ("android/app/build.gradle", "android/app/build.gradle.kts")]
    gradles = [(n, t) for n, t in gradles if t is not None]
    if len(gradles) == 1:
        name, text = gradles[0]
        text = strip_comments(text)
        # Report facts, not values, to avoid disclosing package identifiers.
        if re.search(r'\bapplicationId\s*(?:=\s*)?["\'][^"\']+["\']', text):
            emit("OBSERVED", "APP_ID_LITERAL", "A literal applicationId exists; compare effective variant with installed Play identity.", name)
        else:
            emit("REVIEW", "APP_ID_DYNAMIC", "applicationId not a simple literal; resolve effective variant manually.", name)
        if re.search(r"\bversionCode\s*(?:=\s*)?\d+\b", text):
            emit("OBSERVED", "VERSION_CODE_LITERAL", "A literal versionCode exists; compare effective release version against Play.", name)
        else:
            emit("REVIEW", "VERSION_CODE_DYNAMIC", "versionCode not a simple literal; resolve effective release variant manually.", name)
        emit("REVIEW", "TARGET_AND_SIGNING", "Verify effective SDK, signing continuity, ABI/16 KB requirements and versionCode from artifact and current Play policy.", name)
    else:
        emit("REVIEW", "GRADLE_UNKNOWN", "No unambiguous default app Gradle file; locate the actual build module/variant.")

    return {
        "strategy": strategy,
        "static_blockers": sum(f["level"] == "BLOCKER" for f in findings),
        "findings": findings,
        "release_status": "NOT TESTED",
        "note": "Static triage only. Review dynamic configuration, exact CI, real device, signed upgrade and applicable Play gates before release.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wrapper", type=Path, help="Existing wrapper root; never modified.")
    parser.add_argument("--json", action="store_true", help="Machine-readable report.")
    args = parser.parse_args(argv)
    if not args.wrapper.is_dir():
        print("Invalid wrapper directory.", file=sys.stderr)
        return 1
    result = audit(args.wrapper)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("# Wrap Guard static preflight")
        print(f"Asset strategy: {result['strategy']} | Static blockers: {result['static_blockers']}")
        for finding in result["findings"]:
            where = f" ({finding['file']})" if "file" in finding else ""
            print(f"- [{finding['level']}] {finding['code']}{where}: {finding['message']}")
        print(f"Release: {result['release_status']} — {result['note']}")
    return 2 if result["static_blockers"] else 0


if __name__ == "__main__":
    sys.exit(main())
