import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preflight import audit

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "preflight.py"


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.write("package.json", json.dumps({"dependencies": {"@capacitor/core": "^8.0.0", "@capacitor/android": "^8.0.0"}, "devDependencies": {"@capacitor/cli": "^8.0.0"}}))
        self.write("package-lock.json", "{}")
        self.write("android/app/src/main/AndroidManifest.xml", '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application/></manifest>')
        self.write("android/app/build.gradle", "android { defaultConfig { applicationId 'example.app'\nversionCode 3 } }")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(data, encoding="utf-8")

    def config(self, obj):
        self.write("capacitor.config.json", json.dumps(obj))

    def codes(self, result=None):
        return {f["code"] for f in (result or audit(self.root))["findings"]}

    def test_bundled_index(self):
        self.config({"webDir": "dist"})
        self.write("dist/index.html", "<html><head></head></html>")
        result = audit(self.root)
        self.assertEqual(result["strategy"], "bundled")
        self.assertIn("WEBDIR_INDEX_FOUND", self.codes(result))
        self.assertEqual(result["release_status"], "NOT TESTED")
        self.assertEqual(result["static_blockers"], 0)

    def test_missing_build_is_review_not_false_blocker(self):
        self.config({"webDir": "dist"})
        result = audit(self.root)
        self.assertIn("WEBDIR_INDEX_MISSING", self.codes(result))
        self.assertEqual(result["static_blockers"], 0)

    def test_hosted_review_and_redaction(self):
        self.config({"webDir":"dist","server":{"url":"https://example.test/app/?token=secret","allowNavigation":["*"]}})
        result = audit(self.root)
        self.assertEqual(result["strategy"], "remote")
        self.assertIn("REMOTE_ARCHITECTURE", self.codes(result))
        self.assertIn("NAVIGATION_WILDCARD", self.codes(result))
        self.assertNotIn("secret", json.dumps(result))

    def test_http_loopback_blockers(self):
        self.config({"server":{"url":"http://10.0.2.2:8080"}})
        result = audit(self.root)
        self.assertEqual(result["static_blockers"], 2)
        self.assertTrue({"REMOTE_LOOPBACK","REMOTE_CLEARTEXT"} <= self.codes(result))
        command = subprocess.run([sys.executable, str(SCRIPT), str(self.root), "--json"], capture_output=True, text=True, check=False)
        self.assertEqual(command.returncode, 2)
        self.assertEqual(json.loads(command.stdout)["release_status"], "NOT TESTED")

    def test_ts_not_evaluated(self):
        self.write("capacitor.config.ts", 'throw new Error("do not run me"); export default {webDir:"dist"};')
        self.assertIn("DYNAMIC_CONFIG", self.codes())
        self.assertEqual(audit(self.root)["strategy"], "unknown")

    def test_escape_webdir(self):
        self.config({"webDir":"../other"})
        self.assertIn("WEBDIR_OUTSIDE", self.codes())

    def test_major_mismatch(self):
        self.write("package.json", json.dumps({"dependencies":{"@capacitor/core":"^7.0.0","@capacitor/android":"^8.0.0","@capacitor/cli":"8.0.0"}}))
        self.assertIn("CAP_MAJOR_MISMATCH", self.codes())

    def test_cleartext_and_permission(self):
        self.write("android/app/src/main/AndroidManifest.xml", '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM"/><application android:usesCleartextTraffic="true"/></manifest>')
        self.assertTrue({"MANIFEST_CLEARTEXT","PERMISSIONS_PRESENT"} <= self.codes())

    def test_no_mutation(self):
        self.config({"webDir":"dist"})
        before = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        audit(self.root)
        after = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_invalid_root(self):
        r = subprocess.run([sys.executable,str(SCRIPT),str(self.root/"missing")],capture_output=True,check=False)
        self.assertEqual(r.returncode,1)

    def test_commented_gradle_values_are_ignored(self):
        self.write("android/app/build.gradle", "// applicationId 'a.b'\n/* versionCode 5\n*/\n")
        self.assertTrue({"APP_ID_DYNAMIC", "VERSION_CODE_DYNAMIC"} <= self.codes())

    def test_url_in_string_is_not_a_comment(self):
        self.write("android/app/build.gradle", "def u = 'https://example.test'; versionCode 4")
        self.assertIn("VERSION_CODE_LITERAL", self.codes())

    def test_unusable_webdir_does_not_crash(self):
        for directory in ("a\u0000b", "a" * 5000):
            self.config({"webDir": directory})
            codes = self.codes()
            self.assertTrue(codes & {"WEBDIR_UNREADABLE", "WEBDIR_INDEX_MISSING"})

    def test_bom_config(self):
        self.write("capacitor.config.json", "\ufeff" + json.dumps({"webDir": "dist"}))
        self.assertEqual(audit(self.root)["strategy"], "bundled")

    def test_loopback_range(self):
        for url in ("https://127.0.0.2", "https://[::1]", "https://app.localhost"):
            self.config({"server": {"url": url}})
            self.assertIn("REMOTE_LOOPBACK", self.codes(), url)

    def test_release_risk_flags(self):
        self.config({"webDir": "dist", "android": {"webContentsDebuggingEnabled": True, "allowMixedContent": True, "path": "native"}})
        self.assertTrue({"CONFIG_WEBVIEW_DEBUG", "CONFIG_MIXED_CONTENT", "ANDROID_PATH_CUSTOM"} <= self.codes())


if __name__ == "__main__":
    unittest.main()
